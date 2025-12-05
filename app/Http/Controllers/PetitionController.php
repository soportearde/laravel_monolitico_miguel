<?php

namespace App\Http\Controllers;

use App\Models\Category;
use App\Models\Petition;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class PetitionController extends Controller
{
    public function index()
    {
        $petitions = Petition::orderBy('created_at', 'desc')->paginate(6);
        return view('petitions.index', compact('petitions'));
    }

    public function show($id)
    {
        $petition = Petition::findOrFail($id);
        return view('petitions.show', compact('petition'));
    }

    public function create()
    {
        $categories = Category::all();
        return view('petitions.create', compact('categories'));
    }

    public function store(Request $request)
    {
        $request->validate([
            'title' => 'required|max:255',
            'description' => 'required',
            'destinatary' => 'required',
            'category' => 'required',
            'file' => 'required|file|mimes:jpeg,png,jpg,gif,svg|max:2048',
        ]);

        $input = $request->all();

        try {
            $category = Category::findOrFail($input['category']);
            $user = Auth::user();
            $petition = new Petition($input);
            $petition->user()->associate($user);
            $petition->category()->associate($category);

            $petition->signeds = 0;
            $petition->status = 'pending';

            $response = $petition->save();
            if ($response) {
                $response_file = $this->fileUpload($request, $petition->id);
                if ($response_file){
                    return redirect('/mypetitions');
                }
                return back()->withErrors(['Error creando la petición'])->withInput();
            }

        } catch (\Exception $e){
            return back()->withErrors([$e->getMessage()])->withInput();
        }
        return redirect('/mypetitions');
    }

    private function fileUpload(Request $request, $id)
    {
        if (!$request->hasFile('file')) {
            return false;
        }

        $imageFile = $request->file('file');
        $imageName = time().'.'.$imageFile->getClientOriginalExtension();
        $imageFile->move(public_path('assets/images/petitions'), $imageName);

        $petition = Petition::findOrFail($id);

        $petition->files()->create([
            'name' => $imageName,
            'file_path' => $imageName,
            'petition_id' => $id
        ]);

        return true;
    }

    public function edit($id)
    {
        $petition = Petition::findOrFail($id);

        if ($petition->user_id !== Auth::id()) {
            abort(403);
        }

        $categories = Category::all();

        return view('petitions.edit', compact('petition', 'categories'));
    }

    public function update(Request $request, $id)
    {
        $petition = Petition::findOrFail($id);

        if ($petition->user_id !== Auth::id()) {
            abort(403, 'No tienes permiso para editar esta petición');
        }

        $request->validate([
            'title' => 'required|max:255',
            'description' => 'required',
            'destinatary' => 'required',
            'category' => 'required',
            'file' => 'nullable|file|mimes:jpeg,png,jpg,gif,svg|max:2048',
        ]);

        $petition->title = $request->title;
        $petition->description = $request->description;
        $petition->destinatary = $request->destinatary;
        $petition->category_id = $request->category;

        if ($request->hasFile('file')) {
            $filename = time() . '.' . $request->file->getClientOriginalExtension();
            $request->file->move(public_path('assets/images/petitions'), $filename);

            $petition->files()->create([
                'name' => $filename,
                'file_path' => $filename,
                'petition_id' => $petition->id
            ]);
        }

        $petition->save();

        return redirect()->route('petitions.mine')->with('success', 'Petición actualizada correctamente');
    }

    public function mine()
    {
        $petitions = Petition::where('user_id', Auth::id())
            ->orderBy('created_at', 'desc')
            ->paginate(6);

        return view('petitions.mine', compact('petitions'));
    }

    public function destroy($id)
    {
        $petition = Petition::findOrFail($id);

        if (Auth::id() !== $petition->user_id) {
            abort(403, 'No autorizado.');
        }

        foreach ($petition->files as $file) {
            $path = public_path('assets/images/petitions/' . $file->file_path);
            if (file_exists($path)) {
                unlink($path);
            }
            $file->delete();
        }

        $petition->delete();

        return redirect()->back()->with('success', 'Petición eliminada correctamente.');
    }

    public function bulkDelete(Request $request)
    {
        $request->validate([
            'selected' => 'required|array|min:1'
        ]);

        Petition::whereIn('id', $request->selected)
            ->where('user_id', Auth::id())
            ->delete();

        return back()->with('status', 'Peticiones eliminadas correctamente.');
    }

    public function sign($id)
    {
        try {
            $petition = Petition::findOrFail($id);
            $user = Auth::user();

            if (!$user) {
                return redirect()->route('login')
                    ->with('error', 'Debes iniciar sesión para firmar la petición.');
            }

            if ($petition->signs()->where('user_id', $user->id)->exists()) {
                return redirect()->back()
                    ->with('error', 'Ya has firmado esta petición.');
            }

            $petition->signs()->attach($user->id);

            $petition->signeds = $petition->signeds + 1;
            $petition->save();

            return redirect()->back()
                ->with('success', 'Has firmado la petición correctamente.');

        } catch (\Exception $e) {
            return redirect()->back()
                ->with('error', $e->getMessage());
        }
    }

    public function mySignatures()
    {
        $user = Auth::user();

        $signedPetitions = $user->signedPetitions()
            ->with('files')
            ->get();

        return view('petitions.mysigneds', compact('signedPetitions'));
    }
}
